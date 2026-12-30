// java-kind: test

package com.example;

public class TestKindTest {
    @Test
    void checksTheBanner() {
        banner();
    }

    String banner() {
        return "alpha\n" + "beta\n" + "gamma\n";
    }
}
