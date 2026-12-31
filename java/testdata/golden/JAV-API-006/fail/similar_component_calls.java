// java-kind: library

package com.example;

import java.lang.reflect.Field;

public class SimilarComponentCalls {
    public void run(Class<?> type) {
        type.isRecord();
        type.getComponentType();
        for (Field field : type.getDeclaredFields()) {
            field.setAccessible(true);
        }
    }
}
