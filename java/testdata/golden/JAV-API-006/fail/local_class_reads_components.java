// java-kind: library

package com.example;

import java.lang.reflect.Method;

public class LocalClassReadsComponents {
    public void run(Class<?> type, Method accessor) {
        class Local {
            void read() {
                type.getRecordComponents();
            }
        }
        accessor.setAccessible(true);
    }
}
