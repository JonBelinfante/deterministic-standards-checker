// java-kind: test

package com.example;

public class SpacesOnlyTest {
    @Disabled("   ")
    public void first() {
    }

    @Disabled(" ")
    public void second() {
    }
}
