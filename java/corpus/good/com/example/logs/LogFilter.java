// java-kind: library
// A library that keeps the lines of a log whose level is at or above a minimum level.

package com.example.logs;

import java.util.List;
import java.util.Locale;

/**
 * Filters log lines by their level.
 */
public final class LogFilter {

  /** The levels of a log line, from the least to the most severe. */
  public enum Level {
    DEBUG,
    INFO,
    WARN,
    ERROR
  }

  private final Level minimum;

  /**
   * Creates a filter.
   *
   * @param minimum the lowest level that the filter keeps
   */
  public LogFilter(Level minimum) {
    this.minimum = minimum;
  }

  /**
   * Keeps the lines at or above the minimum level.
   *
   * @param lines log lines that start with a level name, such as {@code WARN disk full}
   * @return the lines to keep, in their order
   */
  public List<String> filterLines(List<String> lines) {
    return lines.stream().filter(this::hasMinimumLevel).toList();
  }

  private boolean hasMinimumLevel(String line) {
    return parseLevel(line).compareTo(minimum) >= 0;
  }

  private Level parseLevel(String line) {
    String word = line.split(" ", 2)[0].toUpperCase(Locale.ROOT);
    for (Level level : Level.values()) {
      if (level.name().equals(word)) {
        return level;
      }
    }
    return Level.INFO;
  }
}
