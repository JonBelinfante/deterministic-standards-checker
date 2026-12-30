// java-kind: application
// Comfort reference file: an application that counts the lines of the files named on its
// command line. It shows a small main that calls the code that does the work.

package com.example.comfort;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.stream.Stream;

/**
 * Counts the lines in the files named on the command line.
 */
public final class LineCounter {

  private static final int EXIT_USAGE = 2;
  private static final int EXIT_UNREADABLE = 1;

  /**
   * Prints the line count of each file, then the total.
   *
   * @param args the paths of the files to count
   */
  public static void main(String[] args) {
    if (args.length == 0) {
      System.err.println("usage: LineCounter FILE...");
      System.exit(EXIT_USAGE);
    }
    try {
      long total = countAll(args);
      System.out.println("total " + total);
    } catch (UncheckedIOException e) {
      System.err.println("cannot read a file: " + e.getMessage());
      System.exit(EXIT_UNREADABLE);
    }
  }

  private static long countAll(String[] names) {
    long total = 0;
    for (String name : names) {
      long count = countLines(Path.of(name));
      System.out.println(count + " " + name);
      total += count;
    }
    return total;
  }

  private static long countLines(Path path) {
    try (Stream<String> lines = Files.lines(path)) {
      return lines.count();
    } catch (IOException e) {
      throw new UncheckedIOException(path.toString(), e);
    }
  }
}
