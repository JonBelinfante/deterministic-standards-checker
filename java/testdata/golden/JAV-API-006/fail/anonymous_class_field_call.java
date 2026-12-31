// java-kind: library

package com.example;

import java.lang.reflect.Method;

public class AnonymousClassFieldCall {
    public void run(Class<?> type, Method accessor) {
        type.getRecordComponents();
        Object holder = new Object() {
            private final Object open = accessor.setAccessible(true);
        };
    }
}
