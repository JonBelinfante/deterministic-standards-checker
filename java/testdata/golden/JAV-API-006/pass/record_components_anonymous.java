// java-kind: library

package com.example;

import java.lang.reflect.RecordComponent;

public class RecordComponentsAnonymous {
    public Runnable create(Class<?> type) {
        return new Runnable() {
            @Override
            public void run() {
                for (RecordComponent component : type.getRecordComponents()) {
                    component.getAccessor().setAccessible(true);
                }
            }
        };
    }
}
