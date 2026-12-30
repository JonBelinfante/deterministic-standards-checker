// java-kind: application
// Comfort reference file: an application that reads a file of "region,amount" lines and
// prints the total for each region. It shows input checks, a map and a method reference.

package com.example.comfort;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Map;
import java.util.TreeMap;

/**
 * Totals sales by region and prints the report.
 */
public final class ReportRunner {

  private static final String SEPARATOR = ",";
  private static final int FIELD_COUNT = 2;
  private static final int EXIT_USAGE = 2;
  private static final int EXIT_BAD_INPUT = 1;

  /**
   * Reads the sales file named by the first argument and prints one line for each region.
   *
   * @param args one argument: the path of the sales file
   */
  public static void main(String[] args) {
    if (args.length != 1) {
      System.err.println("usage: ReportRunner SALES_FILE");
      System.exit(EXIT_USAGE);
    }
    try {
      Map<String, Long> totals = calculateRegionTotals(Path.of(args[0]));
      printReport(totals);
    } catch (IOException | IllegalArgumentException e) {
      System.err.println("cannot build the report: " + e.getMessage());
      System.exit(EXIT_BAD_INPUT);
    }
  }

  private static Map<String, Long> calculateRegionTotals(Path file) throws IOException {
    Map<String, Long> totals = new TreeMap<>();
    for (String line : Files.readAllLines(file)) {
      if (!line.isBlank()) {
        addLine(totals, line);
      }
    }
    return totals;
  }

  private static void addLine(Map<String, Long> totals, String line) {
    String[] fields = line.split(SEPARATOR);
    if (fields.length != FIELD_COUNT) {
      throw new IllegalArgumentException("not a region and an amount: " + line);
    }
    totals.merge(fields[0].strip(), Long.parseLong(fields[1].strip()), Long::sum);
  }

  private static void printReport(Map<String, Long> totals) {
    totals.forEach((region, amount) -> System.out.println(region + ": " + amount));
    long grandTotal = totals.values().stream().mapToLong(Long::longValue).sum();
    System.out.println("total: " + grandTotal);
  }
}
