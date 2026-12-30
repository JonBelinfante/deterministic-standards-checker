// java-kind: test

package com.example;

public class EscapeWhiteSpaceTest {
    @Disabled("\t")
    public void first() {
    }

    @Disabled("\n")
    public void second() {
    }
}
