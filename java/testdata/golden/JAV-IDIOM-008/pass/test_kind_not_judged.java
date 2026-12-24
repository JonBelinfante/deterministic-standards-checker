// java-kind: test

package com.example;

public final class TestKindNotJudgedTest {
    private final String name;
    private final int count;

    public TestKindNotJudgedTest(String name, int count) {
        this.name = name;
        this.count = count;
    }

    public String name() {
        return name;
    }

    public int count() {
        return count;
    }
}
