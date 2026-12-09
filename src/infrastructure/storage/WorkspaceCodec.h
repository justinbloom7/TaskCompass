#pragma once

#include "application/WorkspaceRepository.h"
#include <QJsonObject>
#include <QString>

namespace taskcompass {

QString entityTypeName(EntityKind kind);
QString commandTypeName(CommandOperation operation);
QJsonObject encodeEntity(const EntitySnapshot &entity, int payloadVersion = 3);
EntitySnapshot decodeEntity(const QJsonObject &object, int payloadVersion = 2);
QJsonObject encodeWorkEntry(const WorkEntry &entry);
WorkEntry decodeWorkEntry(const QJsonObject &object);
QString encodeReceiptSnapshot(const WorkspaceReceipt &receipt, bool before, int version = 2);

}
