// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include "domain/Allocation.h"
#include "domain/Context.h"
#include <QDialog>
#include <optional>
#include <vector>

class QCheckBox;
class QComboBox;
class QDateEdit;
class QLineEdit;

class AllocationEditDialog : public QDialog {
public:
   AllocationEditDialog(const taskcompass::Allocation &allocation,
                        const std::vector<taskcompass::Context> &contexts,
                        bool allowSchedule, QWidget *parent = nullptr);
   std::optional<std::string> contextId() const;
   std::optional<std::string> scheduledDate() const;
   std::int64_t priority() const;
private:
   QComboBox *context;
   QCheckBox *dateEnabled;
   QDateEdit *date;
   QLineEdit *priorityValue;
};
