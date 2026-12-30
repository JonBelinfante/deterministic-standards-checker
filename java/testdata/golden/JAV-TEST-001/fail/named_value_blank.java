// java-kind: test

package com.example;

public class NamedValueBlankTest {
    @Disabled(value = " ")
    public void first() {
    }

    @Disabled(value = "")
    public void second() {
    }
}
