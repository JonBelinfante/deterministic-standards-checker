// java-kind: library

package com.example;

import java.lang.reflect.Method;

public class RecordComponentsOuterCalls {
    public Runnable create(Class<?> type, Method accessor) {
        int size = type.getRecordComponents().length;
        class Local {
            void open() {
                accessor.trySetAccessible();
            }
        }
        return new Runnable() {
            @Override
            public void run() {
                accessor.setAccessible(size > 0);
            }
        };
    }
}
