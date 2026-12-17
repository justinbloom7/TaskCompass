// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include "domain/Deadline.h"

#include <QDialog>
#include <optional>
#include <memory>
#include <vector>
#include <QString>

class QCheckBox;
class QComboBox;
class QDateEdit;
class QLabel;
class QLineEdit;
class QTimeEdit;

class DeadlineEditDialog : public QDialog {
public:
   DeadlineEditDialog(taskcompass::Deadline initial, std::string calendarZone,
                      std::shared_ptr<const taskcompass::TimeZoneRules> rules, bool use24HourTime = false,
                      std::vector<std::string> recentZones = {}, QWidget *parent = nullptr);
   std::optional<taskcompass::Deadline> value() const;

private:
   struct ZoneChoice {
      QString region;
      QString city;
      QString identifier;
   };
   void updatePreview();
   void populateCities();
   bool capture();
   std::string calendarZone;
   std::shared_ptr<const taskcompass::TimeZoneRules> rules;
   QCheckBox *dateEnabled;
   QDateEdit *date;
   QCheckBox *timeEnabled;
   QTimeEdit *time;
   QComboBox *mode;
   std::vector<ZoneChoice> availableZones;
   QComboBox *region;
   QComboBox *city;
   QComboBox *recentZone;
   QLineEdit *cityFilter;
   QString selectedZoneId;
   bool zoneSelectionPending = false;
   bool fixedInstantEstablished = false;
   bool fixedLocalEdited = false;
   bool deadlineTimeEdited = false;
   bool initialDeadlineHasTime = false;
   std::optional<taskcompass::CalendarInstant> fixedInstant;
   bool use24HourTime = false;
   QComboBox *fold;
   QLabel *feedback;
   std::optional<taskcompass::Deadline> result;
};
