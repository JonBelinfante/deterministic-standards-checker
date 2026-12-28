// java-kind: test

package com.example;

public class QualifiedNoReasonTest {
    @org.junit.jupiter.api.Disabled
    public void first() {
    }

    @org.junit.Ignore("")
    public void second() {
    }
}
