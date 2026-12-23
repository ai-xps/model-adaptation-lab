# workstream

```
                     precision    recall  f1-score   support

        application       0.00      0.00      0.00         0
           database       0.00      0.00      0.00         0
     infrastructure       0.00      0.00      0.00         0
        integration       1.00      0.95      0.98        22
    identity_access       1.00      1.00      1.00        23
      data_platform       1.00      0.78      0.88        23
security_compliance       0.00      0.00      0.00         0
            unclear       1.00      0.32      0.48        22
     __parse_fail__       0.00      0.00      0.00         0

           accuracy                           0.77        90
          macro avg       0.44      0.34      0.37        90
       weighted avg       1.00      0.77      0.84        90

```

# migration_strategy

```
                precision    recall  f1-score   support

        rehost       0.72      0.95      0.82        22
    replatform       1.00      0.65      0.79        23
      refactor       0.00      0.00      0.00         0
       replace       0.00      0.00      0.00         0
        retain       0.89      0.84      0.86        19
        retire       0.00      0.00      0.00         4
       unknown       1.00      0.32      0.48        22
__parse_fail__       0.00      0.00      0.00         0

      accuracy                           0.66        90
     macro avg       0.45      0.35      0.37        90
  weighted avg       0.86      0.66      0.70        90

```

# source_environment

```
                precision    recall  f1-score   support

       on_prem       0.00      0.00      0.00         0
        vmware       0.00      0.00      0.00         0
 mainframe_zos       0.00      0.00      0.00         0
windows_server       1.00      0.98      0.99        45
         linux       1.00      0.74      0.85        23
        oracle       0.00      0.00      0.00         0
    sql_server       0.00      0.00      0.00         0
    postgresql       0.00      0.00      0.00         0
           aws       0.00      0.00      0.00         0
         azure       0.00      0.00      0.00         0
           gcp       0.00      0.00      0.00         0
       unknown       0.88      0.32      0.47        22
__parse_fail__       0.00      0.00      0.00         0

      accuracy                           0.76        90
     macro avg       0.22      0.16      0.18        90
  weighted avg       0.97      0.76      0.83        90

```

# target_environment

```
                precision    recall  f1-score   support

       on_prem       0.00      0.00      0.00         0
        vmware       0.00      0.00      0.00         0
 mainframe_zos       0.00      0.00      0.00         0
windows_server       0.00      0.00      0.00         0
         linux       1.00      0.70      0.82        23
        oracle       0.00      0.00      0.00         0
    sql_server       0.00      0.00      0.00         0
    postgresql       0.00      0.00      0.00         0
           aws       0.00      0.00      0.00         0
         azure       1.00      0.98      0.99        45
           gcp       0.00      0.00      0.00         0
       unknown       0.78      0.32      0.45        22
__parse_fail__       0.00      0.00      0.00         0

      accuracy                           0.74        90
     macro avg       0.21      0.15      0.17        90
  weighted avg       0.95      0.74      0.81        90

```
