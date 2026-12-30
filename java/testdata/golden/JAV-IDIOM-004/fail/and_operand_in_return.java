// java-kind: library

package com.example;

public class AndOperandInReturn {
    boolean check(Object value) {
        return value instanceof String && ((String) value).isEmpty();
    }
}
