// SPDX-License-Identifier: GPL-3.0-or-later
#include "AllocationEditDialog.h"

#include <QCheckBox>
#include <QComboBox>
#include <QDateEdit>
#include <QDialogButtonBox>
#include <QFormLayout>
#include <QLineEdit>
#include <QRegularExpression>
#include <QRegularExpressionValidator>
#include <QVBoxLayout>

AllocationEditDialog::AllocationEditDialog(const taskcompass::Allocation &allocation,
                                           const std::vector<taskcompass::Context> &contexts,
                                           bool allowSchedule, QWidget *parent)
   : QDialog(parent) {
   setWindowTitle("Allocation");
   auto *layout = new QVBoxLayout(this);
   auto *form = new QFormLayout;
   context = new QComboBox(this);
   context->setObjectName("allocationContext");
   context->addItem("No context", QString());
   for (const auto &value : contexts) {
      if (value.deletedAt) { continue; }
      auto label = QString::fromStdString(value.name);
      if (value.archivedAt) { label += " [archived]"; }
      context->addItem(label, QString::fromStdString(value.id));
   }
   context->setCurrentIndex(std::max(0, context->findData(allocation.contextId
      ? QString::fromStdString(*allocation.contextId) : QString())));
   dateEnabled = new QCheckBox("Explicitly schedule this allocation", this);
   dateEnabled->setObjectName("allocationDateEnabled");
   date = new QDateEdit(this);
   date->setObjectName("allocationScheduledDate");
   date->setCalendarPopup(true);
   date->setDisplayFormat("yyyy-MM-dd");
   date->setDateRange(QDate(1000, 1, 1), QDate(9999, 12, 31));
   dateEnabled->setChecked(allocation.scheduledDate.has_value());
   if (allocation.scheduledDate) { date->setDate(QDate::fromString(QString::fromStdString(*allocation.scheduledDate), Qt::ISODate)); }
   date->setEnabled(allowSchedule && dateEnabled->isChecked());
   dateEnabled->setEnabled(allowSchedule);
   priorityValue = new QLineEdit(QString::number(allocation.priority), this);
   priorityValue->setObjectName("allocationPriority");
   priorityValue->setValidator(new QRegularExpressionValidator(QRegularExpression("[1-9][0-9]{0,18}"), priorityValue));
   form->addRow("Context", context);
   form->addRow(dateEnabled, date);
   form->addRow("Priority (1 is highest)", priorityValue);
   layout->addLayout(form);
   auto *buttons = new QDialogButtonBox(QDialogButtonBox::Save | QDialogButtonBox::Cancel, this);
   layout->addWidget(buttons);
   connect(dateEnabled, &QCheckBox::toggled, date, &QWidget::setEnabled);
   connect(buttons, &QDialogButtonBox::accepted, this, [this]() {
      bool valid = false;
      const auto priority = priorityValue->text().toLongLong(&valid);
      if (valid && priority > 0) { accept(); }
   });
   connect(buttons, &QDialogButtonBox::rejected, this, &QDialog::reject);
}

std::optional<std::string> AllocationEditDialog::contextId() const {
   if (context->currentData().toString().isEmpty()) { return {}; }
   return context->currentData().toString().toStdString();
}
std::optional<std::string> AllocationEditDialog::scheduledDate() const {
   if (!dateEnabled->isChecked()) { return {}; }
   return date->date().toString(Qt::ISODate).toStdString();
}
std::int64_t AllocationEditDialog::priority() const { return priorityValue->text().toLongLong(); }
