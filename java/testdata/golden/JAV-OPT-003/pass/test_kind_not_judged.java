// java-kind: test

package com.example;

public class TestKindNotJudgedTest {
    public String pick(String name, String fallback) {
        return name != null ? name : fallback;
    }
}
