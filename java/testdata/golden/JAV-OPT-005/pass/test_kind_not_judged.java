// java-kind: test

package com.example;

import java.util.Map;

public class TestKindNotJudgedTest {
    public boolean has(Map<String, String> map, String key) {
        return map.get(key) != null;
    }
}
