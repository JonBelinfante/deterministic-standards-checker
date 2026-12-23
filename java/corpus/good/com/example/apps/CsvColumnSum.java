// java-kind: application
// An application that adds up one numeric column of a comma-separated file.

package com.example.apps;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

/**
 * Sums a column of a CSV file.
 */
public final class CsvColumnSum {

  private static final String SEPARATOR = ",";
  private static final int EXIT_USAGE = 2;
  private static final int EXIT_BAD_INPUT = 1;

  /**
   * Prints the sum of one column of the file.
   *
   * @param args two arguments: the path of the file, and the number of the column from 0
   */
  public static void main(String[] args) {
    if (args.length != 2) {
      System.err.println("usage: CsvColumnSum FILE COLUMN");
      System.exit(EXIT_USAGE);
    }
    try {
      int column = Integer.parseInt(args[1]);
      System.out.println(calculateColumnTotal(Path.of(args[0]), column));
    } catch (IOException | IllegalArgumentException e) {
      System.err.println("cannot sum the column: " + e.getMessage());
      System.exit(EXIT_BAD_INPUT);
    }
  }

  private static double calculateColumnTotal(Path file, int column) throws IOException {
    double total = 0;
    for (String line : Files.readAllLines(file)) {
      String[] cells = line.split(SEPARATOR);
      if (column >= cells.length) {
        throw new IllegalArgumentException("no column " + column + " in: " + line);
      }
      total += Double.parseDouble(cells[column]);
    }
    return total;
  }
}
