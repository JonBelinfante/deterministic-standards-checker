// java-kind: test

package com.example;

import java.util.function.Function;

public class TestKindTest {
    @Test
    void parses() {
        parser();
    }

    Function<String, Integer> parser() {
        return x -> Integer.parseInt(x);
    }
}
