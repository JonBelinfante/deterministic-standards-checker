// java-kind: library
// A library that starts a process with Runtime.getRuntime().exec.

package com.example.api;

import java.io.IOException;

/**
 * Starts the programs of the operating system.
 */
public final class Api005RuntimeExec {

  private Api005RuntimeExec() {
  }

  /**
   * Starts a process that lists the files of a directory.
   *
   * @param directory the directory to list
   * @return the process that was started
   * @throws IOException if the process cannot be started
   */
  public static Process listFiles(String directory) throws IOException {
    return Runtime.getRuntime().exec("ls " + directory);
  }
}
