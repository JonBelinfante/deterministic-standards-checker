// java-kind: library
// A library whose comments are prose, a ticketed to-do, and a method named suppressWarnings.

package com.example.comments;

import java.util.List;

/**
 * Counts and removes the warning lines of a build log.
 */
public final class ProseComments {

  private static final String WARNING_PREFIX = "warning:";

  /**
   * Counts the lines that are not warnings.
   *
   * @param lines the lines of the log
   * @return the number of lines that stay
   */
  public int countKept(List<String> lines) {
    // Errors and notes stay; warnings are dropped first;
    int kept = 0;
    for (String line : lines) {
      if (!line.startsWith(WARNING_PREFIX)) {
        kept += 1;
      }
    }
    // TODO(ABC-123): count notes apart from errors
    return kept;
  }

  /**
   * Removes the warning lines.
   *
   * @param lines the lines of the log
   * @return the lines that are not warnings
   */
  public List<String> suppressWarnings(List<String> lines) {
    return lines.stream().filter(line -> !line.startsWith(WARNING_PREFIX)).toList();
  }
}
