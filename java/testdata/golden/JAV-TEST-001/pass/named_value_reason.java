// java-kind: test

package com.example;

public class NamedValueReasonTest {
    @Disabled(value = "why")
    public void first() {
    }

    @Disabled(value = "ABC-123: fails on the build server")
    public void second() {
    }
}
