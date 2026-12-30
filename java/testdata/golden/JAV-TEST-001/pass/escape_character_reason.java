// java-kind: test

package com.example;

public class EscapeCharacterReasonTest {
    @Disabled("\"")
    public void first() {
    }

    @Disabled("\tx")
    public void second() {
    }
}
