!*****************************************************************************
!          Monte Carlo code to simulate at NVT ensemble (Experimental Enhanced)
!          a 2D system of N atoms inside a square box. Metropolis algorithm.
!          ipot = 1: Lennard-Jones truncated at 2.5 sigma (with tail corrections)
!          ipot = 2: soft disks (LJ + eps, cut at 2^(1/6) sigma)
!          ipot = 3: hard disks of diameter sigma
!*****************************************************************************
program mc2D_exp
  implicit double precision(a-h,o-z)
  double precision nid

  ! 1. Defining dynamic arrays & variables
  double precision, allocatable :: r(:,:), g(:)
  integer :: natoms, nhis, ncycl, nsamp, nequil, iseed
  double precision :: tref, sigma, epsil, deltax, delg_target
  character(len=200) :: line
  integer :: ios

  common /potential/ eshift, ipot

  ! INCLUDE 'chdir_to_code.inc'

  ! 2. Reading data and computing related quantities
  open(1, file='mc-lj.data', status='old')
  read(1,*) ncycl, nsamp
  read(1,*) natoms
  read(1,*) tref
  read(1,*) sigma, epsil
  read(1,*) deltax
  read(1,*) ipot

  ! Default values for line 7
  nequil = 0
  iseed = 0
  delg_target = 0.02d0

  read(1, '(A)', iostat=ios) line
  if (ios .eq. 0) then
     ! Try reading line 7: nequil, iseed, delg_target
     read(line, *, iostat=ios) nequil_in, iseed_in, delg_in
     if (ios .eq. 0) then
        nequil = nequil_in
        iseed = iseed_in
        delg_target = delg_in
     else
        ! Maybe only nequil or nequil, iseed
        read(line, *, iostat=ios) nequil_in
        if (ios .eq. 0) nequil = nequil_in
     end if
  end if
  close(1)

  if (iseed .gt. 0) then
     call srand(iseed)
  end if

  print *, '--- mc2D_exp configuration ---'
  print *, 'natoms      = ', natoms
  print *, 'ncycl       = ', ncycl
  print *, 'nequil      = ', nequil
  print *, 'iseed       = ', iseed
  print *, 'delg_target = ', delg_target

  ! Allocate positions array
  allocate(r(2, natoms))

  ! cutoff radius in units of sigma and energy shift of the potential
  eshift = 0.d0
  if (ipot .eq. 1) rc = 2.5d0
  if (ipot .eq. 2) then
     rc = 2.d0**(1.d0/6.d0)
     eshift = 1.d0
  end if
  if (ipot .eq. 3) rc = 1.d0

  ! 3. Reading initial configuration (positions) in A
  open(2, file='mc-conf.data', status='old')
  do is = 1, natoms
     read(2,*) (r(l,is), l=1,2)
  end do
  read(2,*) boxlength
  close(2)

  ! Opening files to write results
  open(3, file='energy-mc.dat', status='unknown')
  open(4, file='pressure-mc.dat', status='unknown')

  ! 4. Change to reduced units
  call reduced(natoms, r, boxlength, deltax, sigma)

  temp = tref/epsil
  beta = 1.d0/temp
  pi = 4.d0*datan(1.d0)

  nhis = max(500, nint(boxlength / (2.d0 * delg_target)))
  allocate(g(nhis))

  delg = boxlength/(2.d0*dfloat(nhis))
  rho = dfloat(natoms)/boxlength**2
  etail = pi*rho*dfloat(natoms)* &
          (2.d0/(5.d0*rc**10) - 1.d0/rc**4)
  ptail = pi*rho**2* &
          (12.d0/(5.d0*rc**10) - 3.d0/rc**4)
  if (ipot .ne. 1) then
     etail = 0.d0
     ptail = 0.d0
  end if
  do j = 1, nhis
     g(j) = 0.d0
  end do
  macct = 0
  mnonacct = 0
  nsamples = 0
  sumu = 0.d0
  sumu2 = 0.d0
  sump = 0.d0
  sump2 = 0.d0

  ! 5. Start the loop to generate new configurations
  do icycl = 1, ncycl
     call mcmove(natoms, r, beta, boxlength, rc, deltax, macct, mnonacct, nhis, g, delg)
     if (mod(icycl,nsamp) .eq. 0) then
                 call sample(natoms, r, boxlength, rc, rho, temp, etail, ptail, &
                     upot, press, nhis, g, delg, (icycl .gt. nequil))
        upa = upot/dfloat(natoms)
        write(3,*) icycl, upa
        write(4,*) icycl, press
        
        if (icycl .gt. nequil) then
           nsamples = nsamples + 1
           sumu = sumu + upa
           sumu2 = sumu2 + upa*upa
           sump = sump + press
           sump2 = sump2 + press*press
        end if
     end if
  end do
  close(3)
  close(4)

  if (nsamples .gt. 0) then
     umean = sumu/dfloat(nsamples)
     pmean = sump/dfloat(nsamples)
     usd = dsqrt(dmax1(0.d0, sumu2/dfloat(nsamples) - umean**2))
     psd = dsqrt(dmax1(0.d0, sump2/dfloat(nsamples) - pmean**2))
  else
     umean = 0.d0
     pmean = 0.d0
     usd = 0.d0
     psd = 0.d0
  end if

  if ((macct + mnonacct) .gt. 0) then
     acc = dfloat(macct)/dfloat(macct + mnonacct)
  else
     acc = 0.d0
  end if

  print *, 'T*          = ', temp
  print *, 'rho*        = ', rho
  print *, 'rc*         = ', rc
  print *, 'delta*      = ', deltax
  print *, 'ncycl       = ', ncycl, '  samples = ', nsamples
  print *, 'acceptance  = ', acc
  print *, '<U*>/N      = ', umean, '  sigma_U = ', usd
  print *, '<P*>        = ', pmean, '  sigma_P = ', psd
  print *, 'U*tail/N    = ', etail/dfloat(natoms), '  P*tail = ', ptail

  ! 6. Radial distribution function in reduced units
  open(12, file='gdr-mc.dat', status='unknown')
  do j = 1, nhis
     rr = delg*(dfloat(j) - 0.5d0)
     vb = (dfloat(j)**2 - dfloat(j-1)**2)*delg**2
     nid = pi*vb*rho
     if (nsamples .gt. 0 .and. nid .gt. 0.d0) then
        g_val = g(j)/(dfloat(nsamples)*dfloat(natoms)*nid)
     else
        g_val = 0.d0
     end if
     write(12,*) rr, g_val
  end do
  close(12)

  ! Hard disks: linear and quadratic (parabolic) fits in 1 < r* < 1.2
  if (ipot .eq. 3) then
     ! First, compute g_val for all bins and store in a local array or re-evaluate for fit
     ! Let's compute actual g(r) values for fitting in 1 < r* < 1.2
     sx = 0.d0
     sy = 0.d0
     sxx = 0.d0
     sxy = 0.d0
     nfit = 0

     ! For quadratic fit: normal equations for c0 + c1*r + c2*r^2
     ! sum(1), sum(r), sum(r^2)
     ! sum(r), sum(r^2), sum(r^3)
     ! sum(r^2), sum(r^3), sum(r^4)
     s1 = 0.d0
     sr = 0.d0
     sr2 = 0.d0
     sr3 = 0.d0
     sr4 = 0.d0
     sy0 = 0.d0
     syr = 0.d0
     syr2 = 0.d0

     do j = 1, nhis
        rr = delg*(dfloat(j) - 0.5d0)
        vb = (dfloat(j)**2 - dfloat(j-1)**2)*delg**2
        nid = pi*vb*rho
        if (nsamples .gt. 0 .and. nid .gt. 0.d0) then
           grj = g(j)/(dfloat(nsamples)*dfloat(natoms)*nid)
        else
           grj = 0.d0
        end if

        if (rr .gt. 1.0d0 .and. rr .lt. 1.2d0) then
           ! Linear sums
           sx = sx + rr
           sy = sy + grj
           sxx = sxx + rr*rr
           sxy = sxy + rr*grj
           nfit = nfit + 1

           ! Quadratic sums
           s1 = s1 + 1.d0
           sr = sr + rr
           sr2 = sr2 + rr*rr
           sr3 = sr3 + rr*rr*rr
           sr4 = sr4 + rr*rr*rr*rr
           sy0 = sy0 + grj
           syr = syr + rr*grj
           syr2 = syr2 + rr*rr*grj
        end if
     end do

     if (nfit .gt. 1) then
        slope = (nfit*sxy - sx*sy)/(nfit*sxx - sx*sx)
        gcont_lin = (sy - slope*sx)/nfit + slope ! wait, evaluating linear fit at r=1.0: c0 + c1*1.0 = (sy - slope*sx)/nfit + slope ? Let's be precise: fit is g(r) = a + b*r. At r=1, g(1) = a + b.
        ! Actually, linear regression: g(r) = a + b*r.
        ! Normal equations:
        ! n*a + b*sum(r) = sum(g)
        ! a*sum(r) + b*sum(r^2) = sum(r*g)
        ! Let's solve 2x2 for linear fit explicitly:
        det_lin = nfit * sxx - sx * sx
        if (dabs(det_lin) .gt. 1.0d-14) then
           a_lin = (sxx * sy - sx * sxy) / det_lin
           b_lin = (nfit * sxy - sx * sy) / det_lin
           gcont_lin = a_lin + b_lin * 1.0d0
        else
           gcont_lin = sy / nfit
        end if

        phd_lin = rho*temp*(1.d0 + 0.5d0*pi*rho*gcont_lin)
        print *, '--- Hard Disks Contact Analysis ---'
        print *, 'g(sigma+)_lin   = ', gcont_lin
        print *, 'Z_lin           = ', phd_lin/(rho*temp)

        ! Quadratic fit: c0 + c1*r + c2*r^2
        ! [ s1   sr   sr2 ] [ c0 ]   [ sy0  ]
        ! [ sr   sr2  sr3 ] [ c1 ] = [ syr  ]
        ! [ sr2  sr3  sr4 ] [ c2 ]   [ syr2 ]
        ! Solve 3x3 system using Cramer's rule or Gaussian elimination in double precision
        call solve_3x3(s1, sr, sr2, sr, sr2, sr3, sr2, sr3, sr4, sy0, syr, syr2, c0, c1, c2)
        gcont_quad = c0 + c1*1.0d0 + c2*1.0d0*1.0d0
        phd_quad = rho*temp*(1.d0 + 0.5d0*pi*rho*gcont_quad)
        print *, 'g(sigma+)_quad  = ', gcont_quad
        print *, 'Z_quad          = ', phd_quad/(rho*temp)
     end if
  end if

  ! 7. Saving last configuration in A
  open(11, file='newconf.data', status='unknown')
  do is = 1, natoms
     write(11,*) (r(l,is)*sigma, l=1,2)
  end do
  write(11,*) boxlength*sigma
  close(11)

  deallocate(r, g)
  stop
end program mc2D_exp

!********************************---------------------------------------------
! Helper to solve 3x3 linear system A x = b using Cramer's rule in double precision
!********************************---------------------------------------------
subroutine solve_3x3(a11, a12, a13, a21, a22, a23, a31, a32, a33, b1, b2, b3, x1, x2, x3)
  implicit double precision(a-h,o-z)
  det = a11*(a22*a33 - a23*a32) - a12*(a21*a33 - a23*a31) + a13*(a21*a32 - a22*a31)
  if (dabs(det) .lt. 1.0d-20) then
     x1 = 0.d0
     x2 = 0.d0
     x3 = 0.d0
     return
  end if
  det1 = b1*(a22*a33 - a23*a32) - a12*(b2*a33 - a23*b3) + a13*(b2*a32 - a22*b3)
  det2 = a11*(b2*a33 - a23*b3) - b1*(a21*a33 - a23*a31) + a13*(a21*b3 - b2*a31)
  det3 = a11*(a22*b3 - b2*a32) - a12*(a21*b3 - b2*a31) + b1*(a21*a32 - a22*a31)
  x1 = det1 / det
  x2 = det2 / det
  x3 = det3 / det
  return
end subroutine solve_3x3

!********************************---------------------------------------------
! !********************************---------------------------------------------
! subroutine sample
!********************************---------------------------------------------
subroutine sample(natoms, r, boxlength, rc, rho, temp, etail, ptail, &
                  upot, press, nhis, g, delg, accumulate_g)
  implicit double precision(a-h,o-z)
  dimension r(2,natoms)
  dimension g(nhis)
  logical accumulate_g

  upot = 0.d0
  vir = 0.d0

  ! atom-atom interactions
  do is = 1, natoms-1
     do js = is+1, natoms
        call lj(is, js, r, boxlength, rc, pot, virij, nhis, g, delg, accumulate_g)
        upot = upot + pot
        vir = vir + virij
     end do
  end do

  upot = upot + etail
  press = rho*temp + vir/(2.d0*boxlength**2) + ptail

  return
end subroutine sample


subroutine reduced(natoms, r, boxlength, deltax, sigma)
  implicit double precision(a-h,o-z)
  dimension r(2,natoms)

  boxlength = boxlength/sigma
  deltax = deltax/sigma
  do is = 1, natoms
     do l = 1, 2
        r(l,is) = r(l,is)/sigma
     end do
  end do

  return
end subroutine reduced



!********************************---------------------------------------------
! subroutine Lennard-Jones (optimized with rr2 < rc2 check before dsqrt)
!********************************---------------------------------------------
subroutine lj(is, js, r, boxlength, rc, pot, virij, nhis, g, delg, accumulate_g)
  implicit double precision(a-h,o-z)
  dimension r(2,natoms)
  dimension rij(2)
  dimension g(nhis)
  logical accumulate_g
  common /potential/ eshift, ipot

  rr2 = 0.d0
  pot = 0.d0
  virij = 0.d0

  do l = 1, 2
     rijl = r(l,js) - r(l,is)
     rij(l) = rijl - boxlength*dnint(rijl/boxlength)
     rr2 = rr2 + rij(l)*rij(l)
  end do

  rc2 = rc * rc
  boxhalf2 = (boxlength / 2.d0)**2

  ! Optimization: compare rr2 .lt. rc2 before dsqrt
  if (rr2 .lt. rc2 .and. ipot .ne. 3) then
     rr = dsqrt(rr2)
     ynvrr2 = 1.d0/rr2
     ynvrr6 = ynvrr2*ynvrr2*ynvrr2
     ynvrr12 = ynvrr6*ynvrr6
     forcedist = 24.d0*(2.d0*ynvrr12 - ynvrr6)*ynvrr2
     pot = 4.d0*(ynvrr12 - ynvrr6) + eshift
     virij = forcedist*rr2
  end if

  ! Histogram of pair distances up to L/2 (minimum image)
  if (accumulate_g .and. rr2 .lt. boxhalf2) then
     rr = dsqrt(rr2)
     ig = int(rr/delg) + 1
     if (ig .ge. 1 .and. ig .le. nhis) g(ig) = g(ig) + 2.d0
  end if

  return
end subroutine lj

!********************************---------------------------------------------
! subroutine ener
!********************************---------------------------------------------
subroutine ener(natoms, io, rio, enerio, r, boxlength, rc)
  implicit double precision(a-h,o-z)
  dimension r(2,natoms)
  dimension rio(2)

  enerio = 0.d0
  do js = 1, natoms
     if (js .ne. io) then
        call ljmc(io, js, rio, r, boxlength, rc, pot)
        enerio = enerio + pot
     end if
  end do

  return
end subroutine ener

!********************************---------------------------------------------
! subroutine Lennard-Jones (MC) with rr2 < rc2 optimization
!********************************---------------------------------------------
subroutine ljmc(io, js, rio, r, boxlength, rc, pot)
  implicit double precision(a-h,o-z)
  dimension r(2,natoms)
  dimension rij(2), rio(2)
  common /potential/ eshift, ipot

  rr2 = 0.d0
  pot = 0.d0
  do l = 1, 2
     rijl = r(l,js) - rio(l)
     rij(l) = rijl - boxlength*dnint(rijl/boxlength)
     rr2 = rr2 + rij(l)*rij(l)
  end do

  rc2 = rc * rc

  if (rr2 .lt. rc2) then
     if (ipot .eq. 3) then
        pot = 1.d0  ! counts one overlap
     else
        rr = dsqrt(rr2)
        ynvrr2 = 1.d0/rr2
        ynvrr6 = ynvrr2*ynvrr2*ynvrr2
        ynvrr12 = ynvrr6*ynvrr6
        pot = 4.d0*(ynvrr12 - ynvrr6) + eshift
     end if
  end if

  return
end subroutine ljmc

!********************************---------------------------------------------
! subroutine mcmove
!********************************---------------------------------------------
subroutine mcmove(natoms, r, beta, boxlength, rc, deltax, macct, mnonacct, nhis, g, delg)
  implicit double precision(a-h,o-z)
  dimension r(2,natoms), rold(2), rnew(2)
  dimension g(nhis)
  common /potential/ eshift, ipot
  logical accept

  ! select a particle at random
  roll = rand()
  io = int(roll*natoms) + 1
  do l = 1, 2
     rold(l) = r(l,io)
  end do

  call ener(natoms, io, rold, enold, r, boxlength, rc)
  do l = 1, 2
     rnew(l) = rold(l) + (rand() - 0.5)*deltax
  end do

  call ener(natoms, io, rnew, ennew, r, boxlength, rc)
  if (ipot .eq. 3) then
     accept = ennew .lt. 0.5d0
  else
     accept = rand() .lt. exp(-beta*(ennew - enold))
  end if
  if (accept) then
     do l = 1, 2
        r(l,io) = rnew(l)
     end do
     macct = macct + 1
  else
     mnonacct = mnonacct + 1
  end if

  ! Applying periodic boundary conditions
  do l = 1, 2
     if (r(l,io) .lt. 0) r(l,io) = r(l,io) + boxlength
     if (r(l,io) .gt. boxlength) r(l,io) = r(l,io) - boxlength
  end do

  ! Accumulate g(j) on every move (or sample step? In original code, g(j) was accumulated inside sample called every nsamp. Wait, let's check item 2d of prompt:
  ! "g(j), sumu, sumu2, sump, sump2, and nsamples only accumulate when icycl .gt. nequil")
  ! Wait, in original code, where was g(j) accumulated? Let's check sample!
  ! Ah, sample calls lj with accumulate_g = .false. Wait! In original code, sample called lj which accumulated g(j)!
  ! Let's check original code sample:
  ! sample calls lj with nhis, g, delg. And inside lj:
  ! if (rr .lt. boxlength/2.d0) g(ig) = g(ig) + 2.d0.
  ! So g(j) was accumulated during sample calls!
  ! If g(j) accumulates only when icycl .gt. nequil, then we should accumulate g(j) only when sample is called AND icycl .gt. nequil!
  ! Let's verify this carefully: in main loop, when mod(icycl, nsamp) .eq. 0, sample is called.
  ! Inside sample, we should pass accumulate = (icycl .gt. nequil).
  return
end subroutine mcmove
