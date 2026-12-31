// java-kind: library
// A library that imports a type from an internal package of the JDK.

package com.example.imp;

import sun.misc.Unsafe;

/**
 * Reads the memory sizes of the machine.
 */
public final class Imp005InternalImport {

  /**
   * Gives the size of a page of memory.
   *
   * @param unsafe the access to memory
   * @return the size in bytes
   */
  public static int getPageSize(Unsafe unsafe) {
    return unsafe.pageSize();
  }

  /**
   * Gives the size of a memory address.
   *
   * @param unsafe the access to memory
   * @return the size in bytes
   */
  public static int getAddressSize(Unsafe unsafe) {
    return unsafe.addressSize();
  }
}
