// java-kind: test

package com.example;

import java.util.List;

public class TestKindNotJudgedTest {
    private final List<String> names;

    public TestKindNotJudgedTest(List<String> names) {
        this.names = names;
    }

    public List<String> names() {
        return names;
    }
}
