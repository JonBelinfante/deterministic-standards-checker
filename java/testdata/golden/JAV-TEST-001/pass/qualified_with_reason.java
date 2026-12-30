// java-kind: test

package com.example;

public class QualifiedWithReasonTest {
    @org.junit.jupiter.api.Disabled("ABC-126: slow on the build server")
    public void first() {
    }

    @org.junit.Ignore("ABC-127: broken on Windows")
    public void second() {
    }
}
