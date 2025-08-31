**DCF Agent**

**Inputs and Outputs to DCP**
- discount rate of risk free, include cash and equivilent and debt
- use the revenue growth rate, get from recent guidance(if available) or from average historic growth,
  - use constant growth for first 5 years, 
  - then next 5 use half of it, 
  - use termainal growth with inflation rate after 10y 
- get all the required info from web
- use py script to calculate that return the intrinsic value from the inputs given
- give a summary of the result in json format, should include:
  - current price
  - intrinsic value
  - growth rate used
  - discount rate used
  - sources links to where all the data came from in a list
  
**Python Code**
- write a python function 'calc_dcf' that takes in all the inputs required for calculating the DCF and returns the output the intrinsic value
