// java-kind: library

package com.example;

public class CastInAndOperand {
    boolean check(Object value) {
        if (value instanceof String && ((String) value).isEmpty()) {
            return true;
        }
        return false;
    }
}
