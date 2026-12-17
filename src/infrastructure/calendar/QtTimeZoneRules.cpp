// SPDX-License-Identifier: GPL-3.0-or-later
#include "QtTimeZoneRules.h"

#include <QByteArray>
#include <QDateTime>
#include <QTimeZone>

#include <stdexcept>

namespace taskcompass {
namespace {

QTimeZone timeZone(std::string_view zone) {
   if (!validIanaZoneName(zone)) {
      throw std::invalid_argument("Invalid IANA time-zone identifier.");
   }
   const QTimeZone result(QByteArray(zone.data(), static_cast<qsizetype>(zone.size())));
   if (!result.isValid()) {
      throw std::invalid_argument("The IANA time zone is unavailable on this system.");
   }
   return result;
}

QDateTime utcDateTime(CalendarInstant instant) {
   static const QTimeZone UTC_ZONE(QByteArrayLiteral("UTC"));
   return QDateTime::fromMSecsSinceEpoch(instant.time_since_epoch().count(), UTC_ZONE);
}

ZoneOffset zoneOffset(const QTimeZone &zone, const QTimeZone::OffsetData &data) {
   if (!data.atUtc.isValid()) { throw std::runtime_error("Time-zone offset data is unavailable."); }
   return {std::chrono::seconds{data.offsetFromUtc}, std::chrono::seconds{data.daylightTimeOffset},
           zone.isDaylightTime(data.atUtc)};
}

}

ZoneOffset QtTimeZoneRules::offsetAt(std::string_view zone, CalendarInstant instant) const {
   const auto zoneValue = timeZone(zone);
   return zoneOffset(zoneValue, zoneValue.offsetData(utcDateTime(instant)));
}

std::vector<ZoneTransition> QtTimeZoneRules::transitions(std::string_view zone, CalendarInstant from,
                                                        CalendarInstant to) const {
   const auto zoneValue = timeZone(zone);
   const auto transitions = zoneValue.transitions(utcDateTime(from), utcDateTime(to));
   std::vector<ZoneTransition> result;
   for (const auto &transition : transitions) {
      const auto offset = zoneOffset(zoneValue, transition);
      const CalendarInstant instant(TimeOfDay{transition.atUtc.toMSecsSinceEpoch()});
      if (instant > from) {
         result.push_back({instant, offset});
      }
   }
   return result;
}

}
