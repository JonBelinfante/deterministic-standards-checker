// java-kind: test

package com.example;

public class ConstantReasonTest {
    private static final String SLOW = "ABC-150: slow";

    @Disabled(SLOW)
    public void first() {
    }

    @Disabled(Reasons.SLOW)
    public void second() {
    }
}
