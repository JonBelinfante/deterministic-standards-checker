// java-kind: library
// A library that imports a type from an internal package of the JDK.

package com.example.imp;

import com.sun.net.httpserver.HttpServer;

/**
 * Reads the address of a small web server.
 */
public final class Imp005InternalImport {

  /**
   * Gives the port that a server listens on.
   *
   * @param server the server
   * @return the port number
   */
  public static int getServerPort(HttpServer server) {
    return server.getAddress().getPort();
  }

  /**
   * Gives the host name that a server listens on.
   *
   * @param server the server
   * @return the host name
   */
  public static String getServerHost(HttpServer server) {
    return server.getAddress().getHostName();
  }
}
