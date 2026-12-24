// java-kind: library

package com.example;

public class NotASimpleName {
    private Object field;

    int measure(Holder holder) {
        if (this.field instanceof String) {
            return ((String) this.field).length();
        }
        if (holder.get() instanceof String) {
            return ((String) holder.get()).length();
        }
        if (holder.item instanceof String) {
            return ((String) holder.item).length();
        }
        return 0;
    }
}
