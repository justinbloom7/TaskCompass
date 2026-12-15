// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include "domain/Deadline.h"

#include <QDialog>
#include <optional>
#include <memory>

class QCheckBox;
class QComboBox;
class QDateEdit;
class QLabel;
class QTimeEdit;

class DeadlineEditDialog : public QDialog {
public:
   DeadlineEditDialog(taskcompass::Deadline initial, std::string calendarZone,
                      std::shared_ptr<const taskcompass::TimeZoneRules> rules, QWidget *parent = nullptr);
   std::optional<taskcompass::Deadline> value() const;

private:
   void updatePreview();
   bool capture();
   std::string calendarZone;
   std::shared_ptr<const taskcompass::TimeZoneRules> rules;
   QCheckBox *dateEnabled;
   QDateEdit *date;
   QCheckBox *timeEnabled;
   QTimeEdit *time;
   QComboBox *mode;
   QComboBox *zone;
   QComboBox *fold;
   QLabel *feedback;
   std::optional<taskcompass::Deadline> result;
};
