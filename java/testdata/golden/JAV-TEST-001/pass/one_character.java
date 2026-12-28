// java-kind: test

package com.example;

public class OneCharacterTest {
    @Disabled("x")
    public void first() {
    }

    @Disabled(" x ")
    public void second() {
    }

    @Ignore("1")
    public void third() {
    }
}
