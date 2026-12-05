// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include "domain/Calendar.h"

namespace taskcompass {

class QtTimeZoneRules final : public TimeZoneRules {
public:
   ZoneOffset offsetAt(std::string_view zone, CalendarInstant instant) const override;
   std::vector<ZoneTransition> transitions(std::string_view zone, CalendarInstant from,
                                           CalendarInstant to) const override;
};

}
