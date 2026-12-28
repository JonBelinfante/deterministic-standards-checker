// java-kind: test

package com.example;

public class LookalikeNamesTest {
    @DisabledOnOs(OS.WINDOWS)
    public void first() {
    }

    @DisabledIf("isSlow")
    public void second() {
    }

    @Ignored
    public void third() {
    }

    @com.example.Disabled.Marker
    public void fourth() {
    }

    @Test
    public void fifth() {
    }
}
