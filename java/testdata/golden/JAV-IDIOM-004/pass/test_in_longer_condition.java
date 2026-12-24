// java-kind: library

package com.example;

public class TestInLongerCondition {
    int measure(Object value, boolean flag) {
        if (flag && value instanceof String) {
            return ((String) value).length();
        }
        return 0;
    }
}
