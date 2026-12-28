// java-kind: library
// A library with a stream chain of seven calls after stream().

package com.example.lambda;

import java.util.List;
import java.util.Locale;

/**
 * Reads the words of a block list.
 */
public final class Lambda005LongStreamChain {

  /**
   * Reads the blocked words from the lines of a file.
   *
   * @param lines the lines, where a line that starts with # is a comment
   * @return the words in lower case, sorted, each once
   */
  public static List<String> readWords(List<String> lines) {
    return lines.stream()
        .map(String::strip)
        .filter(line -> !line.isEmpty())
        .filter(line -> !line.startsWith("#"))
        .map(line -> line.toLowerCase(Locale.ROOT))
        .distinct()
        .sorted()
        .toList();
  }
}
