// java-kind: library

package com.example;

import java.lang.reflect.Method;

public class RecordComponentsInnerCalls {
    public Runnable create(Class<?> type, Method accessor) {
        accessor.setAccessible(true);
        return new Runnable() {
            @Override
            public void run() {
                type.getRecordComponents();
            }
        };
    }
}
