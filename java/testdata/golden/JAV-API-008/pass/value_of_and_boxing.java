// java-kind: library

package com.example;

public class ValueOfAndBoxing {
    public Integer run(int value) {
        Integer boxed = Integer.valueOf(value);
        Long other = 5L;
        Boolean flag = Boolean.valueOf(true);
        Double ratio = Double.valueOf("1.5");
        return boxed + other.intValue() + (flag ? 1 : 0) + ratio.intValue();
    }
}
