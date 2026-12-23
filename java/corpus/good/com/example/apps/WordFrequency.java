// java-kind: application
// An application that prints the most common words of a text file, with their counts.

package com.example.apps;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.function.Function;
import java.util.regex.Pattern;
import java.util.stream.Collectors;

/**
 * Counts the words of a text file and prints the most common ones.
 */
public final class WordFrequency {

  private static final int TOP_COUNT = 10;
  private static final int EXIT_USAGE = 2;
  private static final int EXIT_UNREADABLE = 1;
  private static final Pattern NON_LETTERS = Pattern.compile("[^a-z]+");

  /**
   * Prints the most common words of the file named by the first argument.
   *
   * @param args one argument: the path of a text file
   */
  public static void main(String[] args) {
    if (args.length != 1) {
      System.err.println("usage: WordFrequency TEXT_FILE");
      System.exit(EXIT_USAGE);
    }
    try {
      String text = Files.readString(Path.of(args[0]));
      for (String line : findTopWords(text)) {
        System.out.println(line);
      }
    } catch (IOException e) {
      System.err.println("cannot read " + args[0] + ": " + e.getMessage());
      System.exit(EXIT_UNREADABLE);
    }
  }

  private static List<String> findTopWords(String text) {
    Map<String, Long> counts =
        NON_LETTERS.splitAsStream(text.toLowerCase(Locale.ROOT))
            .filter(word -> !word.isEmpty())
            .collect(Collectors.groupingBy(Function.identity(), Collectors.counting()));
    return counts.entrySet().stream()
        .sorted(Map.Entry.comparingByValue(Comparator.reverseOrder()))
        .limit(TOP_COUNT)
        .map(entry -> entry.getKey() + " " + entry.getValue())
        .toList();
  }
}
