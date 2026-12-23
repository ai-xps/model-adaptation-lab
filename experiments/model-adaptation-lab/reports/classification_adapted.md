# workstream

```
                     precision    recall  f1-score   support

        application       0.00      0.00      0.00         0
           database       0.00      0.00      0.00         0
     infrastructure       0.00      0.00      0.00         0
        integration       1.00      1.00      1.00        22
    identity_access       1.00      0.83      0.90        23
      data_platform       1.00      0.96      0.98        23
security_compliance       0.00      0.00      0.00         0
            unclear       1.00      1.00      1.00        22
     __parse_fail__       0.00      0.00      0.00         0

           accuracy                           0.94        90
          macro avg       0.44      0.42      0.43        90
       weighted avg       1.00      0.94      0.97        90

```

# migration_strategy

```
                precision    recall  f1-score   support

        rehost       1.00      1.00      1.00        22
    replatform       1.00      0.83      0.90        23
      refactor       0.00      0.00      0.00         0
       replace       0.00      0.00      0.00         0
        retain       0.90      1.00      0.95        19
        retire       1.00      0.25      0.40         4
       unknown       1.00      1.00      1.00        22
__parse_fail__       0.00      0.00      0.00         0

      accuracy                           0.92        90
     macro avg       0.61      0.51      0.53        90
  weighted avg       0.98      0.92      0.94        90

```

# source_environment

```
                precision    recall  f1-score   support

       on_prem       0.00      0.00      0.00         0
        vmware       0.00      0.00      0.00         0
 mainframe_zos       0.00      0.00      0.00         0
windows_server       1.00      0.91      0.95        45
         linux       1.00      0.91      0.95        23
        oracle       0.00      0.00      0.00         0
    sql_server       0.00      0.00      0.00         0
    postgresql       0.00      0.00      0.00         0
           aws       0.00      0.00      0.00         0
         azure       0.00      0.00      0.00         0
           gcp       0.00      0.00      0.00         0
       unknown       0.96      1.00      0.98        22
__parse_fail__       0.00      0.00      0.00         0

      accuracy                           0.93        90
     macro avg       0.23      0.22      0.22        90
  weighted avg       0.99      0.93      0.96        90

```

# target_environment

```
                precision    recall  f1-score   support

       on_prem       0.00      0.00      0.00         0
        vmware       0.00      0.00      0.00         0
 mainframe_zos       0.00      0.00      0.00         0
windows_server       0.00      0.00      0.00         0
         linux       1.00      0.83      0.90        23
        oracle       0.00      0.00      0.00         0
    sql_server       0.00      0.00      0.00         0
    postgresql       0.00      0.00      0.00         0
           aws       0.00      0.00      0.00         0
         azure       1.00      0.91      0.95        45
           gcp       0.00      0.00      0.00         0
       unknown       0.88      1.00      0.94        22
__parse_fail__       0.00      0.00      0.00         0

      accuracy                           0.91        90
     macro avg       0.22      0.21      0.21        90
  weighted avg       0.97      0.91      0.94        90

```
