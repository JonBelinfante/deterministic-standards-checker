// java-kind: application
// An application that prints the prime numbers up to a limit, using a sieve.

package com.example.apps;

import java.util.ArrayList;
import java.util.List;

/**
 * Lists the primes up to a limit.
 */
public final class PrimeLister {

  private static final int EXIT_USAGE = 2;

  /**
   * Prints each prime number up to the limit, one on each line.
   *
   * @param args one argument: the limit, as a whole number
   */
  public static void main(String[] args) {
    if (args.length != 1) {
      System.err.println("usage: PrimeLister LIMIT");
      System.exit(EXIT_USAGE);
    }
    try {
      int limit = Integer.parseInt(args[0]);
      findPrimes(limit).forEach(System.out::println);
    } catch (NumberFormatException e) {
      System.err.println("the limit must be a whole number: " + e.getMessage());
      System.exit(EXIT_USAGE);
    }
  }

  private static List<Integer> findPrimes(int limit) {
    boolean[] composite = new boolean[limit + 1];
    List<Integer> primes = new ArrayList<>();
    for (int candidate = 2; candidate <= limit; candidate++) {
      if (!composite[candidate]) {
        primes.add(candidate);
        markMultiples(composite, candidate);
      }
    }
    return primes;
  }

  private static void markMultiples(boolean[] composite, int prime) {
    for (int multiple = prime * prime; multiple < composite.length; multiple += prime) {
      composite[multiple] = true;
    }
  }
}
