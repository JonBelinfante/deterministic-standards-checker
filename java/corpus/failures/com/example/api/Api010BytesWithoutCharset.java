// java-kind: library
// A library that calls getBytes() on a String with no character set.

package com.example.api;

/**
 * Checks that messages fit in a packet.
 */
public final class Api010BytesWithoutCharset {

  private static final int PACKET_SIZE = 512;

  /**
   * Checks the size of a message.
   *
   * @param message the text of the message
   * @return true if the message fits in one packet
   */
  public static boolean isWithinPacket(String message) {
    return message.getBytes().length <= PACKET_SIZE;
  }
}
