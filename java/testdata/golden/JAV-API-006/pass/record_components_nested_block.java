// java-kind: library

package com.example;

import java.lang.reflect.Method;

public class RecordComponentsNestedBlock {
    public void run(Class<?> type, Method accessor, boolean open) {
        type.getRecordComponents();
        if (open) {
            accessor.setAccessible(true);
            {
                accessor.setAccessible(false);
            }
        }
    }
}
