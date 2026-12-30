// java-kind: application
// An application that copies the lines of standard input that contain a given text.

package com.example.apps;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;

/**
 * Prints the lines of a log that contain a text, as grep does.
 */
public final class LogGrep {

  private static final int EXIT_USAGE = 2;
  private static final int EXIT_NO_MATCH = 1;

  /**
   * Reads standard input and prints each line that contains the first argument.
   *
   * @param args one argument: the text to look for
   */
  public static void main(String[] args) {
    if (args.length != 1) {
      System.err.println("usage: LogGrep TEXT < LOG_FILE");
      System.exit(EXIT_USAGE);
    }
    try {
      int found = copyMatches(args[0]);
      if (found == 0) {
        System.exit(EXIT_NO_MATCH);
      }
    } catch (IOException e) {
      throw new UncheckedIOException("cannot read standard input", e);
    }
  }

  private static int copyMatches(String text) throws IOException {
    int found = 0;
    try (BufferedReader reader =
        new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8))) {
      String line = reader.readLine();
      while (line != null) {
        if (line.contains(text)) {
          System.out.println(line);
          found++;
        }
        line = reader.readLine();
      }
    }
    return found;
  }
}
