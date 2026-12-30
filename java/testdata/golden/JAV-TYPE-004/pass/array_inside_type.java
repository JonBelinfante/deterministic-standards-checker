// java-kind: library

package com.example;

import java.util.List;

public class ArrayInsideType {
    private List<String[]> rows;
    private Class<?> type = String[].class;

    Object[] copy(Object value) {
        return (Object[]) value;
    }
}
