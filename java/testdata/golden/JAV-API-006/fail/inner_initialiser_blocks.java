// java-kind: library

package com.example;

import java.lang.reflect.Method;

public class InnerInitialiserBlocks {
    public void run(Class<?> type, Method accessor) {
        type.getRecordComponents();
        class Local {
            {
                accessor.setAccessible(true);
            }
        }
        Object holder = new Object() {
            {
                accessor.setAccessible(true);
            }
        };
    }
}
