// java-kind: library
// A library with a small client for a status service, left half finished.

package com.example.poor;

import java.util.Date;
import java.util.HashMap;
import java.util.Map;

/**
 * Asks a service for its status.
 */
public class HalfFinishedClient {

  /** The last status that was read, or null before the first read. */
  public String lastStatus;

  private final Map cache = new HashMap<>();

  private Date lastCheck;

  /**
   * Gives the status of a service.
   *
   * @param name the name of the service
   * @return the status text, or null if the status is not known
   */
  public String fetchStatus(String name) {
    // TODO: make this call the server
    Object known = cache.get(name);
    if (known != null) {
      return (String) known;
    }
    // System.out.println("no status for " + name);
    return null;
  }

  /**
   * Notes the time of the latest check.
   */
  public void markChecked() {
    lastCheck = new Date();
  }

  /**
   * Sends a ping to a service.
   *
   * @param name the name of the service
   * @throws Exception if the ping fails
   */
  public void sendPing(String name) throws Exception {
    if (name.isEmpty()) {
      throw new Exception("no name");
    }
  }
}
