// java-kind: library
// A library that works with dates through Date and Calendar, as code did before java.time.

package com.example.legacy;

import java.text.ParseException;
import java.text.SimpleDateFormat;
import java.util.Calendar;
import java.util.Date;

/**
 * Adds, counts, formats and parses days.
 */
public class OldDateHandling {

  private static final long MILLIS_PER_DAY = 86400000l;

  /**
   * Adds days to a date.
   *
   * @param start the date to start from
   * @param days the number of days to add
   * @return the new date
   */
  public Date addDays(Date start, int days) {
    Calendar calendar = Calendar.getInstance();
    calendar.setTime(start);
    calendar.add(Calendar.DAY_OF_MONTH, days);
    return calendar.getTime();
  }

  /**
   * Counts the whole days between two dates.
   *
   * @param from the earlier date
   * @param to the later date
   * @return the number of days
   */
  public long countDaysBetween(Date from, Date to) {
    return (to.getTime() - from.getTime()) / (24 * 60 * 60 * 1000);
  }

  /**
   * Tells whether a date is more than a day in the past.
   *
   * @param date the date to test
   * @return true if the date is older than a day
   */
  public boolean isOlderThanDay(Date date) {
    return new Date().getTime() - date.getTime() > MILLIS_PER_DAY;
  }

  /**
   * Parses a date written as year, month and day.
   *
   * @param text the text to parse
   * @return the date, or null if the text is not a date
   */
  public Date parseDate(String text) {
    SimpleDateFormat format = new SimpleDateFormat("yyyy-MM-dd");
    try {
      return format.parse(text);
    } catch (ParseException e) {
      return null;
    }
  }
}
