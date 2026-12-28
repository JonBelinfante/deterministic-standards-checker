// java-kind: test

package com.example;

public class TextBlockBlankTest {
    @Disabled("""
        """)
    public void first() {
    }

    @Disabled("""

        """)
    public void second() {
    }
}
