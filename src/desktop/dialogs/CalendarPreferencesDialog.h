// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include "domain/UserPreferences.h"
#include <QDialog>
#include <array>

class QCheckBox;
class QComboBox;
class QLineEdit;

class CalendarPreferencesDialog : public QDialog {
public:
   explicit CalendarPreferencesDialog(const taskcompass::DatasetPlanning &planning, QWidget *parent = nullptr);
   taskcompass::DatasetPlanning value() const;

private:
   taskcompass::DatasetPlanning original;
   QComboBox *zone;
   QComboBox *firstWeekday;
   std::array<QCheckBox *, 7> workingDays;
   QCheckBox *capacityEnabled;
   QLineEdit *capacity;
};
