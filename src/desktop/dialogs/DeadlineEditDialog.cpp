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
QString timeFormat(bool use24HourTime) { return use24HourTime ? QStringLiteral("HH:mm") : QStringLiteral("h:mm AP"); }
QString dstText(taskcompass::ZoneOffset offset) {
   return offset.daylightSaving ? QStringLiteral("Daylight saving time is in effect")
                                : QStringLiteral("Daylight saving time is not in effect");
}
}

DeadlineEditDialog::DeadlineEditDialog(taskcompass::Deadline initial, std::string calendarZoneValue,
                                       std::shared_ptr<const taskcompass::TimeZoneRules> timeZoneRules,
                                       bool use24HourTimeValue, std::vector<std::string> recentZones,
                                       QWidget *parent)
   : QDialog(parent), calendarZone(std::move(calendarZoneValue)), rules(std::move(timeZoneRules)),
     use24HourTime(use24HourTimeValue) {
   initialDeadlineHasTime = initial.dueTime.has_value();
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
   time->setDisplayFormat(timeFormat(use24HourTime));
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
   recentZone = new QComboBox(this);
   recentZone->setObjectName("deadlineRecentTimeZones");
   recentZone->addItem("Choose a recent time zone…", QString());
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
   for (const auto &zone : recentZones) {
      const auto identifier = QString::fromStdString(zone);
      if (taskcompass::validIanaZoneName(zone)
          && std::ranges::any_of(availableZones, [&](const auto &item) { return item.identifier == identifier; })
          && recentZone->findData(identifier) < 0) {
         recentZone->addItem(identifier, identifier);
      }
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
         fixedInstant = taskcompass::joinUtc({*initial.dueDate, parsed});
         fixedInstantEstablished = true;
         local = taskcompass::civilAt(*rules, *initial.dueTimeZone, *fixedInstant);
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
   const int recentIndex = recentZone->findData(selectedZoneId);
   if (recentIndex >= 0) { recentZone->setCurrentIndex(recentIndex); }
   if (fixedInstantEstablished && rules) {
      try {
         const taskcompass::CivilDateTime local{civilDate(date->date()),
            std::chrono::milliseconds(time->time().msecsSinceStartOfDay())};
         const auto occurrences = taskcompass::resolveLocalTime(*rules, selectedZoneId.toStdString(), local).occurrences;
         if (occurrences.size() > 1) {
            const auto occurrence = std::find(occurrences.begin(), occurrences.end(), *fixedInstant);
            if (occurrence != occurrences.end()) { fold->setCurrentIndex(static_cast<int>(std::distance(occurrences.begin(), occurrence))); }
         }
      } catch (const std::exception &) { }
   }
   const bool fixedEnabled = timeEnabled->isChecked() && dateEnabled->isChecked() && mode->currentIndex() == 0;
   region->setEnabled(fixedEnabled);
   city->setEnabled(fixedEnabled);
   cityFilter->setEnabled(fixedEnabled);
   recentZone->setEnabled(fixedEnabled && recentZone->count() > 1);
   form->addRow(dateEnabled, date);
   form->addRow(timeEnabled, time);
   form->addRow("Time behavior", mode);
   form->addRow("Recent zones", recentZone);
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
      recentZone->setEnabled(fixed && recentZone->count() > 1);
      if (enabled && mode->currentIndex() != 1) { mode->setCurrentIndex(0); }
      updatePreview();
   });
   connect(mode, &QComboBox::currentIndexChanged, this, [this](int index) {
      const bool fixed = dateEnabled->isChecked() && timeEnabled->isChecked() && index == 0;
      region->setEnabled(fixed); city->setEnabled(fixed); cityFilter->setEnabled(fixed);
      recentZone->setEnabled(fixed && recentZone->count() > 1);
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
   connect(recentZone, &QComboBox::currentIndexChanged, this, [this](int index) {
      const auto identifier = recentZone->itemData(index).toString();
      if (identifier.isEmpty()) { return; }
      const auto parts = identifier.split('/');
      const auto regionName = parts.size() > 1 ? parts.front() : QString("Other");
      const int regionIndex = region->findData(regionName);
      if (regionIndex < 0) { return; }
      cityFilter->clear();
      region->setCurrentIndex(regionIndex);
      const int cityIndex = city->findData(identifier);
      if (cityIndex > 0) { city->setCurrentIndex(cityIndex); }
   });
   connect(city, &QComboBox::currentIndexChanged, this, [this](int index) {
      const auto identifier = city->itemData(index).toString();
      if (!identifier.isEmpty()) {
         const auto oldZone = selectedZoneId.toStdString();
         std::optional<taskcompass::CalendarInstant> instant;
         if (fixedInstantEstablished && mode->currentIndex() == 0) {
            instant = fixedInstant;
            if (fixedLocalEdited) {
               try {
                  const taskcompass::CivilDateTime local{civilDate(date->date()),
                     std::chrono::milliseconds(time->time().msecsSinceStartOfDay())};
                  const auto resolution = taskcompass::resolveLocalTime(*rules, oldZone, local);
                  if (!resolution.occurrences.empty()) {
                     const auto choice = resolution.occurrences.size() > 1
                        ? static_cast<std::size_t>(fold->currentData().toInt()) : std::size_t{0};
                     if (choice < resolution.occurrences.size()) { instant = resolution.occurrences[choice]; }
                     else { instant.reset(); }
                  } else { instant.reset(); }
               } catch (const std::exception &) { instant.reset(); }
            }
         }
         selectedZoneId = identifier;
         zoneSelectionPending = false;
         const QSignalBlocker recentBlocker(recentZone);
         recentZone->setCurrentIndex(std::max(0, recentZone->findData(identifier)));
         if (instant && rules) {
            try {
               const auto converted = taskcompass::civilAt(*rules, identifier.toStdString(), *instant);
               const QSignalBlocker dateBlocker(date);
               const QSignalBlocker timeBlocker(time);
               date->setDate(qDate(converted.date));
               const auto millis = std::chrono::duration_cast<std::chrono::milliseconds>(converted.time).count();
               time->setTime(QTime(0, 0).addMSecs(static_cast<int>(millis)));
               fixedInstant = instant;
               fixedLocalEdited = false;
               const auto target = taskcompass::resolveLocalTime(*rules, identifier.toStdString(), converted);
               if (target.occurrences.size() > 1) {
                  const auto occurrence = std::find(target.occurrences.begin(), target.occurrences.end(), *instant);
                  if (occurrence != target.occurrences.end()) {
                     const QSignalBlocker foldBlocker(fold);
                     fold->setCurrentIndex(static_cast<int>(std::distance(target.occurrences.begin(), occurrence)));
                  }
               }
            } catch (const std::exception &) { fixedInstant.reset(); }
         }
      }
      updatePreview();
   });
   connect(cityFilter, &QLineEdit::textChanged, this, [this]() { populateCities(); });
   connect(date, &QDateEdit::dateChanged, this, [this]() { fixedLocalEdited = true; updatePreview(); });
   connect(time, &QTimeEdit::timeChanged, this, [this]() {
      fixedLocalEdited = true;
      deadlineTimeEdited = true;
      updatePreview();
   });
   connect(fold, &QComboBox::currentIndexChanged, this, [this]() { fixedLocalEdited = true; updatePreview(); });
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
   const auto displayTime = time->time().toString(timeFormat(use24HourTime));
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
      feedback->setText(QString("Floating time keeps %1 as a wall-clock time in dataset calendar zone %2. It is not a fixed instant.")
                        .arg(displayTime, QString::fromStdString(calendarZone)));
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
         const bool secondSelected = fold->currentData().toInt() == 1;
         const auto selectedOffset = secondSelected ? secondOffset : firstOffset;
         feedback->setText(QString("Ambiguous local time in %1. Selected: %2 occurrence at %3 (%4; %5). First occurrence: %6 (%7; %8). Second occurrence: %9 (%10; %11).")
            .arg(QString::fromStdString(zoneId), secondSelected ? QStringLiteral("Second") : QStringLiteral("First"),
                 displayTime, offsetText(selectedOffset.total), dstText(selectedOffset), displayTime,
                 offsetText(firstOffset.total), dstText(firstOffset), displayTime,
                 offsetText(secondOffset.total), dstText(secondOffset)));
         return;
      }
      fold->setVisible(false);
      const auto offset = rules->offsetAt(zoneId, resolution.occurrences.front());
      feedback->setText(QString("%1 in %2 (%3). %4.").arg(displayTime, QString::fromStdString(zoneId),
         offsetText(offset.total), dstText(offset)));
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
         const auto preserveSubminute = initialDeadlineHasTime && !deadlineTimeEdited;
         const auto enteredTime = time->time();
         const auto milliseconds = preserveSubminute ? enteredTime.msecsSinceStartOfDay()
            : QTime(enteredTime.hour(), enteredTime.minute()).msecsSinceStartOfDay();
         const auto local = taskcompass::CivilDateTime{*next.dueDate, std::chrono::milliseconds(milliseconds)};
         if (mode->currentIndex() == 1) {
            next.dueTime = local.time;
            next.dueTimeMode = taskcompass::DueTimeMode::FLOATING;
         } else {
            if (zoneSelectionPending) { throw std::invalid_argument("Choose a city in the selected region."); }
            const auto zoneId = selectedZoneId.toStdString();
            if (!rules || !taskcompass::validIanaZoneName(zoneId)) { throw std::invalid_argument("Choose a valid IANA zone."); }
            if (fixedInstantEstablished && fixedInstant && !fixedLocalEdited) {
               const auto utc = taskcompass::splitUtc(*fixedInstant);
               next = {utc.date, utc.time, taskcompass::DueTimeMode::FIXED, zoneId};
               taskcompass::validateDeadline(next);
               result = next;
               return true;
            }
            const auto localResolution = taskcompass::resolveLocalTime(*rules, zoneId, local);
            if (localResolution.occurrences.empty()) { throw std::invalid_argument("The selected fixed local time falls in a daylight-saving gap."); }
            const std::optional<std::size_t> occurrence = localResolution.occurrences.size() > 1
               ? std::optional(static_cast<std::size_t>(fold->currentData().toInt())) : std::nullopt;
            if (preserveSubminute) {
               const auto index = occurrence.value_or(0);
               if (index >= localResolution.occurrences.size()) {
                  throw std::invalid_argument("The selected local time occurrence is unavailable.");
               }
               const auto utc = taskcompass::splitUtc(localResolution.occurrences[index]);
               next = {utc.date, utc.time, taskcompass::DueTimeMode::FIXED, zoneId};
               taskcompass::validateDeadline(next);
            } else {
               next = taskcompass::fixedDeadline(*rules, zoneId, local, occurrence);
            }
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
