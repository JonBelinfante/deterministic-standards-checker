// java-kind: library

package com.example;

public class CastInLeftOperand {
    boolean check(Object value) {
        if (((String) value).isEmpty() && value instanceof String) {
            return true;
        }
        return false;
    }
}
