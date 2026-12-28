// java-kind: test

package com.example;

public class SharesLineWithReasonTest {
    @Disabled("ABC-140: slow") public void first() {
    }

    static class Inner { @Disabled("ABC-141: slow") void second() { } }
}
