// SPDX-License-Identifier: GPL-3.0-or-later
#include "DeadlineEditDialog.h"

#include <QCheckBox>
#include <QComboBox>
#include <QDateEdit>
#include <QDateTime>
#include <QDialogButtonBox>
#include <QFormLayout>
#include <QLabel>
#include <QLineEdit>
#include <QSignalBlocker>
#include <QTimeEdit>
#include <QVBoxLayout>
#include <QTimeZone>

#include <chrono>
#include <cmath>
#include <stdexcept>
#include <tuple>
#include <algorithm>

namespace {
QDate qDate(taskcompass::CivilDate date) {
   return QDate(static_cast<int>(date.year()), static_cast<unsigned>(date.month()), static_cast<unsigned>(date.day()));
}
taskcompass::CivilDate civilDate(const QDate &date) {
   return taskcompass::CivilDate{std::chrono::year(date.year()), std::chrono::month(date.month()), std::chrono::day(date.day())};
}
QString offsetText(std::chrono::seconds offset) {
   const auto minutes = std::chrono::duration_cast<std::chrono::minutes>(offset).count();
   const auto magnitude = std::abs(minutes);
   return QString("UTC%1%2:%3").arg(minutes < 0 ? "−" : "+")
      .arg(magnitude / 60, 2, 10, QLatin1Char('0')).arg(magnitude % 60, 2, 10, QLatin1Char('0'));
}
}

DeadlineEditDialog::DeadlineEditDialog(taskcompass::Deadline initial, std::string calendarZoneValue,
                                       std::shared_ptr<const taskcompass::TimeZoneRules> timeZoneRules,
                                       QWidget *parent)
   : QDialog(parent), calendarZone(std::move(calendarZoneValue)), rules(std::move(timeZoneRules)) {
   setWindowTitle("Task Deadline");
   resize(520, 310);
   auto *layout = new QVBoxLayout(this);
   auto *form = new QFormLayout;
   dateEnabled = new QCheckBox("Set deadline date", this);
   dateEnabled->setObjectName("deadlineDateEnabled");
   date = new QDateEdit(this);
   date->setObjectName("deadlineDate");
   date->setCalendarPopup(true);
   date->setDisplayFormat("yyyy-MM-dd");
   date->setDateRange(QDate(1000, 1, 1), QDate(9999, 12, 31));
   timeEnabled = new QCheckBox("Include a time", this);
   timeEnabled->setObjectName("deadlineTimeEnabled");
   time = new QTimeEdit(this);
   time->setObjectName("deadlineTime");
   time->setDisplayFormat("HH:mm:ss.zzz");
   time->setTime(QTime(9, 0));
   mode = new QComboBox(this);
   mode->setObjectName("deadlineTimeMode");
   mode->addItems({"Fixed to an IANA time zone", "Floating in the dataset calendar zone"});
   region = new QComboBox(this);
   region->setObjectName("deadlineTimeZoneRegion");
   region->setMaxVisibleItems(16);
   city = new QComboBox(this);
   city->setObjectName("deadlineTimeZoneCity");
   city->setMaxVisibleItems(16);
   cityFilter = new QLineEdit(this);
   cityFilter->setObjectName("deadlineTimeZoneSearch");
   cityFilter->setPlaceholderText("Filter cities or time-zone names");
   selectedZoneId = QString::fromStdString(calendarZone);
   for (const auto &id : QTimeZone::availableTimeZoneIds()) {
      const auto value = QString::fromLatin1(id);
      if (!taskcompass::validIanaZoneName(value.toStdString())) { continue; }
      const auto parts = value.split('/');
      availableZones.push_back({parts.size() > 1 ? parts.front() : QString("Other"),
         parts.size() > 1 ? parts.mid(1).join('/') : value, value});
   }
   if (taskcompass::validIanaZoneName(calendarZone)
       && std::ranges::none_of(availableZones, [&](const auto &item) { return item.identifier == selectedZoneId; })) {
      const auto parts = selectedZoneId.split('/');
      availableZones.push_back({parts.size() > 1 ? parts.front() : QString("Other"),
         parts.size() > 1 ? parts.mid(1).join('/') : selectedZoneId, selectedZoneId});
   }
   std::ranges::sort(availableZones, [](const auto &left, const auto &right) {
      return std::tie(left.region, left.city, left.identifier) < std::tie(right.region, right.city, right.identifier);
   });
   for (const auto &item : availableZones) {
      if (region->findData(item.region) < 0) { region->addItem(item.region, item.region); }
   }
   fold = new QComboBox(this);
   fold->setObjectName("deadlineFoldOccurrence");
   fold->addItem("First occurrence", 0);
   fold->addItem("Second occurrence", 1);
   feedback = new QLabel(this);
   feedback->setObjectName("deadlineZoneFeedback");
   feedback->setWordWrap(true);
   dateEnabled->setChecked(initial.dueDate.has_value());
   date->setDate(initial.dueDate ? qDate(*initial.dueDate) : QDate::currentDate());
   timeEnabled->setChecked(initial.dueTime.has_value());
   if (initial.dueTime) {
      const auto parsed = *initial.dueTime;
      auto local = taskcompass::CivilDateTime{*initial.dueDate, parsed};
      if (initial.dueTimeMode == taskcompass::DueTimeMode::FIXED && initial.dueTimeZone && rules) {
         local = taskcompass::civilAt(*rules, *initial.dueTimeZone,
            taskcompass::joinUtc({*initial.dueDate, parsed}));
         selectedZoneId = QString::fromStdString(*initial.dueTimeZone);
      } else if (initial.dueTimeMode == taskcompass::DueTimeMode::FLOATING) {
         mode->setCurrentIndex(1);
      }
      date->setDate(qDate(local.date));
      const auto milliseconds = std::chrono::duration_cast<std::chrono::milliseconds>(local.time).count();
      time->setTime(QTime(0, 0).addMSecs(static_cast<int>(milliseconds)));
   }
   date->setEnabled(dateEnabled->isChecked());
   timeEnabled->setEnabled(dateEnabled->isChecked());
   time->setEnabled(timeEnabled->isChecked() && dateEnabled->isChecked());
   mode->setEnabled(timeEnabled->isChecked() && dateEnabled->isChecked());
   const auto selectedParts = selectedZoneId.split('/');
   const auto initialRegion = selectedParts.size() > 1 ? selectedParts.front() : QString("Other");
   const int regionIndex = region->findData(initialRegion);
   region->setCurrentIndex(regionIndex >= 0 ? regionIndex : 0);
   populateCities();
   const bool fixedEnabled = timeEnabled->isChecked() && dateEnabled->isChecked() && mode->currentIndex() == 0;
   region->setEnabled(fixedEnabled);
   city->setEnabled(fixedEnabled);
   cityFilter->setEnabled(fixedEnabled);
   form->addRow(dateEnabled, date);
   form->addRow(timeEnabled, time);
   form->addRow("Time behavior", mode);
   form->addRow("Region", region);
   form->addRow("City", city);
   form->addRow("Filter cities", cityFilter);
   form->addRow("DST fold", fold);
   layout->addLayout(form);
   layout->addWidget(feedback);
   auto *buttons = new QDialogButtonBox(QDialogButtonBox::Save | QDialogButtonBox::Cancel, this);
   layout->addWidget(buttons);
   connect(dateEnabled, &QCheckBox::toggled, this, [this](bool enabled) {
      date->setEnabled(enabled); timeEnabled->setEnabled(enabled);
      if (!enabled) { timeEnabled->setChecked(false); }
      updatePreview();
   });
   connect(timeEnabled, &QCheckBox::toggled, this, [this](bool enabled) {
      time->setEnabled(enabled); mode->setEnabled(enabled);
      const bool fixed = enabled && dateEnabled->isChecked() && mode->currentIndex() == 0;
      region->setEnabled(fixed); city->setEnabled(fixed); cityFilter->setEnabled(fixed);
      if (enabled && mode->currentIndex() != 1) { mode->setCurrentIndex(0); }
      updatePreview();
   });
   connect(mode, &QComboBox::currentIndexChanged, this, [this](int index) {
      const bool fixed = dateEnabled->isChecked() && timeEnabled->isChecked() && index == 0;
      region->setEnabled(fixed); city->setEnabled(fixed); cityFilter->setEnabled(fixed);
      fold->setVisible(index == 0);
      updatePreview();
   });
   connect(region, &QComboBox::currentIndexChanged, this, [this]() {
      const auto parts = selectedZoneId.split('/');
      const auto currentZoneRegion = parts.size() > 1 ? parts.front() : QString("Other");
      zoneSelectionPending = region->currentData().toString() != currentZoneRegion;
      populateCities();
      updatePreview();
   });
   connect(city, &QComboBox::currentIndexChanged, this, [this](int index) {
      const auto identifier = city->itemData(index).toString();
      if (!identifier.isEmpty()) {
         selectedZoneId = identifier;
         zoneSelectionPending = false;
      }
      updatePreview();
   });
   connect(cityFilter, &QLineEdit::textChanged, this, [this]() { populateCities(); });
   connect(date, &QDateEdit::dateChanged, this, &DeadlineEditDialog::updatePreview);
   connect(time, &QTimeEdit::timeChanged, this, &DeadlineEditDialog::updatePreview);
   connect(fold, &QComboBox::currentIndexChanged, this, &DeadlineEditDialog::updatePreview);
   connect(buttons, &QDialogButtonBox::accepted, this, [this]() { if (capture()) { accept(); } });
   connect(buttons, &QDialogButtonBox::rejected, this, &QDialog::reject);
   fold->setVisible(timeEnabled->isChecked() && mode->currentIndex() == 0);
   updatePreview();
}

std::optional<taskcompass::Deadline> DeadlineEditDialog::value() const { return result; }

void DeadlineEditDialog::populateCities() {
   const auto selected = selectedZoneId;
   const auto selectedRegion = region->currentData().toString();
   const auto filter = cityFilter->text().trimmed();
   const QSignalBlocker blocker(city);
   city->clear();
   city->addItem("Choose a city…", QString());
   for (const auto &item : availableZones) {
      if (item.region != selectedRegion) { continue; }
      if (!filter.isEmpty() && !item.city.contains(filter, Qt::CaseInsensitive)
          && !item.identifier.contains(filter, Qt::CaseInsensitive)) { continue; }
      city->addItem(item.city, item.identifier);
   }
   const int index = city->findData(selected);
   city->setCurrentIndex(index >= 0 ? index : 0);
}

void DeadlineEditDialog::updatePreview() {
   if (!dateEnabled->isChecked()) {
      feedback->setText("No deadline. Clearing the date also clears any time, mode and zone.");
      fold->setVisible(false);
      return;
   }
   if (!timeEnabled->isChecked()) {
      feedback->setText("Date-only deadline. No due time is stored.");
      fold->setVisible(false);
      return;
   }
   if (mode->currentIndex() == 1) {
      feedback->setText(QString("Floating time keeps %1 as a wall-clock time and interprets it in the dataset calendar zone (%2). It is not a fixed instant.")
                        .arg(time->time().toString("HH:mm:ss"), QString::fromStdString(calendarZone)));
      fold->setVisible(false);
      return;
   }
   if (zoneSelectionPending) {
      feedback->setText("Choose a city in the selected region. The saved time zone has not changed.");
      fold->setVisible(false);
      return;
   }
   const auto zoneId = selectedZoneId.toStdString();
   if (!rules || !taskcompass::validIanaZoneName(zoneId)) {
      feedback->setText("Choose a valid Region/City IANA time zone.");
      fold->setVisible(true);
      return;
   }
   const auto local = taskcompass::CivilDateTime{civilDate(date->date()),
      std::chrono::milliseconds(time->time().msecsSinceStartOfDay())};
   try {
      const auto resolution = taskcompass::resolveLocalTime(*rules, zoneId, local);
      if (resolution.occurrences.empty()) {
         fold->setVisible(false);
         feedback->setText("This local time falls in a daylight-saving gap and cannot be saved as fixed. Choose a valid time.");
         return;
      }
      if (resolution.occurrences.size() > 1) {
         fold->setVisible(true);
         const auto firstOffset = rules->offsetAt(zoneId, resolution.occurrences.front());
         const auto secondOffset = rules->offsetAt(zoneId, resolution.occurrences.back());
         feedback->setText(QString("Ambiguous daylight-saving fold. Select the intended occurrence: %1 (%2) or %3 (%4).")
            .arg(time->time().toString("HH:mm:ss"), offsetText(firstOffset.total),
                 time->time().toString("HH:mm:ss"), offsetText(secondOffset.total)));
         return;
      }
      fold->setVisible(false);
      const auto offset = rules->offsetAt(zoneId, resolution.occurrences.front());
      feedback->setText(QString("Fixed instant: %1 %2 in %3.").arg(time->time().toString("HH:mm:ss"),
         offsetText(offset.total), QString::fromStdString(zoneId)));
   } catch (const std::exception &error) {
      fold->setVisible(false);
      feedback->setText(QString("Time-zone rules are unavailable: %1").arg(QString::fromUtf8(error.what())));
   }
}

bool DeadlineEditDialog::capture() {
   try {
      taskcompass::Deadline next;
      if (dateEnabled->isChecked()) { next.dueDate = civilDate(date->date()); }
      if (dateEnabled->isChecked() && timeEnabled->isChecked()) {
         const auto local = taskcompass::CivilDateTime{*next.dueDate,
            std::chrono::milliseconds(time->time().msecsSinceStartOfDay())};
         if (mode->currentIndex() == 1) {
            next.dueTime = local.time;
            next.dueTimeMode = taskcompass::DueTimeMode::FLOATING;
         } else {
            if (zoneSelectionPending) { throw std::invalid_argument("Choose a city in the selected region."); }
            const auto zoneId = selectedZoneId.toStdString();
            if (!rules || !taskcompass::validIanaZoneName(zoneId)) { throw std::invalid_argument("Choose a valid IANA zone."); }
            const auto localResolution = taskcompass::resolveLocalTime(*rules, zoneId, local);
            if (localResolution.occurrences.empty()) { throw std::invalid_argument("The selected fixed local time falls in a daylight-saving gap."); }
            const std::optional<std::size_t> occurrence = localResolution.occurrences.size() > 1
               ? std::optional(static_cast<std::size_t>(fold->currentData().toInt())) : std::nullopt;
            next = taskcompass::fixedDeadline(*rules, zoneId, local, occurrence);
         }
      }
      taskcompass::validateDeadline(next);
      result = next;
      return true;
   } catch (const std::exception &error) {
      feedback->setText(QString::fromUtf8(error.what()));
      return false;
   }
}
