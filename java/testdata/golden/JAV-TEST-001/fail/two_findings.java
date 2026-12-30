// java-kind: test

package com.example;

public class TwoFindingsTest {
    @Disabled
    public void first() {
    }

    @Disabled("ABC-160: slow")
    public void second() {
    }

    @Ignore("")
    public void third() {
    }
}
