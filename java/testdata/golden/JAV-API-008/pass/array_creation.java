// java-kind: library

package com.example;

public class ArrayCreation {
    public Object[] run() {
        Integer[] first = new Integer[3];
        Long[] second = new Long[] {1L, 2L};
        Character[][] third = new Character[2][2];
        return new Object[] {first, second, third};
    }
}
