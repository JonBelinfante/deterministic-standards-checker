// java-kind: library

package com.example;

import java.lang.reflect.Method;

public class RecordComponentsLocalClass {
    public void run(Class<?> type, Method accessor) {
        type.getRecordComponents();
        class Local {
            void open() {
                accessor.setAccessible(true);
            }
        }
    }
}
