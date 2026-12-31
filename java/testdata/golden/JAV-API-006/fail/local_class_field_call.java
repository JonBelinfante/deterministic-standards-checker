// java-kind: library

package com.example;

import java.lang.reflect.Method;

public class LocalClassFieldCall {
    public void run(Class<?> type, Method accessor) {
        type.getRecordComponents();
        class Local {
            private final Object open = accessor.setAccessible(true);
        }
    }
}
