// SPDX-License-Identifier: GPL-3.0-or-later
#include "CalendarPreferencesDialog.h"

#include <QCheckBox>
#include <QComboBox>
#include <QCompleter>
#include <QDialogButtonBox>
#include <QFormLayout>
#include <QLineEdit>
#include <QLabel>
#include <QRegularExpressionValidator>
#include <QVBoxLayout>
#include <QTimeZone>

#include <limits>

CalendarPreferencesDialog::CalendarPreferencesDialog(const taskcompass::DatasetPlanning &planning,
                                                       QWidget *parent)
   : QDialog(parent), original(planning) {
   setWindowTitle("Calendar Preferences");
   resize(480, 360);
   auto *layout = new QVBoxLayout(this);
   auto *form = new QFormLayout;
   zone = new QComboBox(this);
   zone->setObjectName("calendarPreferencesZone");
   zone->setEditable(true);
   zone->setInsertPolicy(QComboBox::NoInsert);
   zone->addItem(QString::fromStdString(planning.calendarZone));
   for (const auto &id : QTimeZone::availableTimeZoneIds()) {
      const auto value = QString::fromLatin1(id);
      if (value != zone->itemText(0)) { zone->addItem(value); }
   }
   auto *zoneCompleter = new QCompleter(zone->model(), zone);
   zoneCompleter->setFilterMode(Qt::MatchContains);
   zoneCompleter->setCaseSensitivity(Qt::CaseInsensitive);
   zone->setCompleter(zoneCompleter);
   firstWeekday = new QComboBox(this);
   firstWeekday->setObjectName("calendarFirstWeekday");
   const QStringList weekdays = {"Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"};
   for (int index = 0; index < weekdays.size(); ++index) { firstWeekday->addItem(weekdays.at(index), index + 1); }
   firstWeekday->setCurrentIndex(std::clamp(planning.firstWeekday, 1, 7) - 1);
   form->addRow("Dataset time zone", zone);
   form->addRow("First weekday", firstWeekday);
   auto *workdays = new QWidget(this);
   auto *daysLayout = new QVBoxLayout(workdays);
   daysLayout->setContentsMargins(0, 0, 0, 0);
   static constexpr const char *DAY_NAMES[] = {"Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"};
   for (std::size_t day = 0; day < workingDays.size(); ++day) {
      workingDays[day] = new QCheckBox(DAY_NAMES[day], workdays);
      workingDays[day]->setChecked((planning.workingDayMask & (1u << day)) != 0);
      daysLayout->addWidget(workingDays[day]);
   }
   form->addRow("Working days (advisory)", workdays);
   capacityEnabled = new QCheckBox("Set advisory daily capacity", this);
   capacityEnabled->setObjectName("calendarCapacityEnabled");
   capacity = new QLineEdit(this);
   capacity->setObjectName("calendarCapacity");
   capacity->setValidator(new QRegularExpressionValidator(QRegularExpression("[1-9][0-9]{0,18}"), capacity));
   capacityEnabled->setChecked(planning.dailyCapacity.has_value());
   capacity->setText(planning.dailyCapacity ? QString::number(*planning.dailyCapacity) : QString());
   capacity->setEnabled(capacityEnabled->isChecked());
   form->addRow(capacityEnabled);
   form->addRow("Allocation count", capacity);
   layout->addLayout(form);
   auto *advisory = new QLabel("Working days and capacity are advisory. They never prevent scheduling or change allocation state, priority or order.", this);
   advisory->setObjectName("calendarPreferencesAdvisory");
   layout->addWidget(advisory);
   auto *buttons = new QDialogButtonBox(QDialogButtonBox::Save | QDialogButtonBox::Cancel, this);
   buttons->setObjectName("calendarPreferencesButtons");
   layout->addWidget(buttons);
   connect(capacityEnabled, &QCheckBox::toggled, capacity, &QWidget::setEnabled);
   connect(buttons, &QDialogButtonBox::accepted, this, [this]() {
      if (!taskcompass::validIanaZoneName(zone->currentText().trimmed().toStdString())) { return; }
      if (capacityEnabled->isChecked()) {
         bool valid = false;
         const auto number = capacity->text().toLongLong(&valid);
         if (!valid || number <= 0) { return; }
      }
      accept();
   });
   connect(buttons, &QDialogButtonBox::rejected, this, &QDialog::reject);
}

taskcompass::DatasetPlanning CalendarPreferencesDialog::value() const {
   auto result = original;
   result.calendarZone = zone->currentText().trimmed().toStdString();
   result.firstWeekday = firstWeekday->currentData().toInt();
   result.workingDayMask = 0;
   for (std::size_t day = 0; day < workingDays.size(); ++day) {
      if (workingDays[day]->isChecked()) { result.workingDayMask |= (1u << day); }
   }
   result.dailyCapacity.reset();
   if (capacityEnabled->isChecked()) { result.dailyCapacity = capacity->text().toLongLong(); }
   return result;
}
