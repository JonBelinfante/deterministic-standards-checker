// java-kind: library

package com.example;

public class EachBoxedType {
    boolean ofInteger(Integer a, Integer b) {
        return a == b;
    }

    boolean ofLong(Long a, Long b) {
        return a == b;
    }

    boolean ofShort(Short a, Short b) {
        return a == b;
    }

    boolean ofByte(Byte a, Byte b) {
        return a == b;
    }

    boolean ofCharacter(Character a, Character b) {
        return a == b;
    }

    boolean ofBoolean(Boolean a, Boolean b) {
        return a == b;
    }

    boolean ofFloat(Float a, Float b) {
        return a != b;
    }

    boolean ofDouble(Double a, Double b) {
        return a != b;
    }
}
