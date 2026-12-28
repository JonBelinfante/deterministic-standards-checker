// java-kind: library
// A library that calls toLowerCase() with no locale.

package com.example.api;

/**
 * Tidies email addresses before they are compared.
 */
public final class Api009LowerCaseWithoutLocale {

  /**
   * Normalises an address.
   *
   * @param address the address as it was typed
   * @return the address in lower case, with no white space round it
   */
  public static String normaliseAddress(String address) {
    return address.strip().toLowerCase();
  }
}
