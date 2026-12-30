// java-kind: application
// An application that ends the process in main only, with a method named finalizeOrder.

package com.example.apis;

import java.io.IOException;
import java.util.List;
import java.util.Locale;

/**
 * Prints each order given on the command line in its final form.
 */
public final class ExitInMain {

  private static final int USAGE_ERROR = 64;

  /**
   * Runs the program.
   *
   * @param args the orders to finalise
   */
  public static void main(String[] args) {
    if (args.length == 0) {
      System.err.println("usage: ExitInMain ORDER...");
      System.exit(USAGE_ERROR);
    }
    for (String order : args) {
      System.out.println(finalizeOrder(order));
    }
    System.exit(0);
  }

  static String finalizeOrder(String order) {
    return order.strip().toUpperCase(Locale.ROOT);
  }

  static Process startEcho(String text) throws IOException {
    return new ProcessBuilder(List.of("echo", text)).start();
  }
}
